import { Icon56ErrorOutline } from '@vkontakte/icons';
import { observer } from 'mobx-react';
import * as React from 'react';

import { Button, Container, Page, Typography } from 'components/common';
import { useRootStore } from 'store/globals/root';

import s from './LoadError.module.scss';

const LoadError: React.FC = () => {
  const { reload } = useRootStore();

  return (
    <Page
      shouldSendPageStat={false}
      footer={
        <Button size="large" onClick={reload}>
          Попробовать ещё раз
        </Button>
      }
    >
      <Container className={s.root}>
        <div className={s.root__content}>
          <div className={s.root__icon}>
            <Icon56ErrorOutline />
          </div>
          <Typography tag="title" size="large" className={s.root__title}>
            Не удалось загрузить данные
          </Typography>
          <Typography className={s.root__description}>
            Проверьте соединение и попробуйте ещё раз
          </Typography>
        </div>
      </Container>
    </Page>
  );
};

export default observer(LoadError);
